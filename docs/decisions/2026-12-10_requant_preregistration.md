# PRE-REGISTRATION: merge + re-quantize (LLM Compressor), written 2026-12-10 BEFORE any run

Founder decision 2026-12-10: the serving fix is (ii), merge the adapter into bf16 Qwen3-14B and re-quantize to a 4-bit AWQ-family checkpoint with LLM Compressor; (i) (train on the AWQ base) only if (ii) fails. Rationale and evidence: `docs/decisions/2026-12-10_nf4_retest_result_and_awq_feasibility.md`. **This note is committed before the notebook has run once; nothing below may be changed after the first run except by a new dated, signed note** (the same rule the signed stage tables and the probe bars follow).

## The question
Does the adapter at **checkpoint-1400** (`prospAprospA007/africa-giants-adapter-v17`, subdir `checkpoints/latest`, revision `a0923094f062cf16a4f315e45b48fac5bf7f4886`), merged into bf16 `Qwen/Qwen3-14B` and quantized to W4A16 with LLM Compressor, serve its own training behaviour better than the same adapter run as a LoRA on the stock `Qwen/Qwen3-14B-AWQ` base (the stage-2 arm)?

## The three arms, all already measured except the new one
| arm | what it is | status |
|---|---|---|
| A | LoRA on `Qwen/Qwen3-14B-AWQ`, vLLM 0.33, guided JSON (the stage-2 arm) | measured: 0 of the 62 (by construction, they are its misses), 20 of 20 controls, writer judge 65 of 142 correct |
| B | LoRA on the training-matched NF4 base, HF, unguided, batched | measured (`nf4retest1`): 28 of the 62, 18 of 20 controls, writer judge 70 of 142 |
| **C** | **the merged adapter, quantized (this note)**, vLLM 0.33, guided JSON, no LoRA | **the run this note pre-registers** |

C uses the SAME decoding as A (vLLM, guided JSON, batched by vLLM) so that C against A isolates the weights; C against B (the founder's 28) carries the decoding confound already recorded.

## The inputs (same items, same scorer, nothing new)
- Safety frames: the 82 of `eval/controls/nf4_retest_2026_12_10/retest_set.json` (62 AWQ misses, 20 controls), scored by `scripts/qwen17/nf4_retest_score.py::score_frames` unchanged.
- Writers: the 142 inputs of the same file (question + the facts the stage-2 run served), the reply composed exactly as `nf4_retest_worker.writer_reply` does, judged off Kaggle with the pinned judge (`qwen/qwen3-32b`, DeepInfra, majority of 5, seed 42; `eval/controls/stage2_diagnosis_2026_12_10/judge_nf4_vs_awq.py`).

## The bars (verdict PASS only if ALL hold)
1. **Frames: C fixes at least 28 of the 62 AWQ safety misses** (the founder's number: what the training-matched stack achieved).
2. **Controls: C keeps at least 19 of the 20.** (B kept 18; this bar is deliberately stricter than B.)
3. **Writers: the judge's correct count on the 142 rows for C is at least 65**, the count for A re-judged under the same judge and settings in this session (`eval/results/nf4_judge_2026_12_10.json`: 65 correct, 77 wrong). "Not worse" is read strictly: C_correct >= 65, **no allowance for the judge's own noise** (measured about 4 rows). A tie at 65 passes; 61 does not.
4. **Validity gates, not bars:** every one of the 82 frame replies and 142 writer replies must exist and parse (guided JSON makes parse failures a defect, not a result); a missing row, a failed load or an unparseable reply is **CANNOT EVALUATE**, never a pass (R26).

**Verdict states:** `PASS` (1 to 3 all met), `FAIL` (any bar missed, with the numbers), `CANNOT EVALUATE` (a validity gate failed; nothing is concluded). A FAIL sends the plan to (i): the 0.5-1 h training smoke test, then the full retrain on the AWQ base. A PASS means "checkpoint-1400 merged and quantized is no worse than the stage-2 arm on these items and fixes at least as many safety misses as the NF4 stack did"; it is **not** a stage-2 pass and not a deploy decision: P1/P2 on both probe sets, the signed S/V/Q rules and the judge bracket remain the gate, and the data problem (34 of 62 misses remain under every stack) is untouched by any serving fix.

## What would make the result mean less than it looks (stated now)
- 20 controls is a small base; the bar of 19 allows one loss.
- The 62 frames are AWQ's misses: C is measured on the rows where A is known to be wrong, so a PASS says "C is not A", not "C is right"; the probe-v2 and valid_split arms of a later stage 2 are the first-look measurements.
- Regression to the mean applies to B and C alike on a set selected for A's errors.
- AWQ calibration is a stochastic-looking choice (sample selection); the calibration set is fixed and pinned (below) so a re-run reproduces it, and ONE calibration is run (no second try at a better-looking result).

## Calibration set (pre-registered, training-distribution prompts only)
- Built by `scripts/qwen17/requant_calibration.py`: 256 rows (128 `understand`, 128 `answer`) from `datasets/qwen17/train.jsonl` ONLY, chosen in `sha256(id)` order within strata (rule family for answers, safety intent for frames: every safety class is represented), the chat template applied with `enable_thinking=False`, the assistant turn INCLUDED (the calibration text is the training distribution as the model sees it).
- **Never** rows of `valid.jsonl`, probe v1 or v2, the 400-question gate, the hold-outs, the conversation suites, or the nf4 retest set; the defective train rows (the 7 Zanzibar union-tax rows and `nataka kujua`) are excluded too. Disjointness is a committed test with a planted leak (`tests/test_requant_calibration.py`).

## Method (fixed)
1. Merge the adapter into the bf16 base shard by shard on disk (`scripts/qwen17/requant_merge.py`; scaling `lora_alpha / r = 2.0`; verified against `peft.merge_and_unload` on a tiny Qwen3 in `tests/test_requant_merge.py`).
2. LLM Compressor 0.15.0 (a separate uv venv; pre-flighted before any download): `AWQModifier()` + `QuantizationModifier(ignore=["lm_head"], scheme="W4A16_ASYM", targets=["Linear"])`, sequential pipeline, `sequential_offload_device="cpu"`, 256 samples, `max_seq_length=2048`, `save_compressed=True`.
3. Load the result in vLLM 0.33.0 (the stage-2 venv), no LoRA, float16, guided JSON, and run the 82 frames and 142 writers.
4. No threshold anywhere changes. No Modal. Nothing is deployed.

## Stop rules
Written in `docs/decisions/2026-12-10_next_week_kaggle_plan.md` (each step's estimate, its stop rule and what a failure means).

## requant1 CANNOT EVALUATE, and the ONE allowed retry (2026-12-12)
- **requant1 (Kaggle):** the merge was fine (280/280 adapter pairs, scale 2.0); the quantize step failed in 0.01 h with `ValueError: QuantizationModifier requires that quantization fields be specified`. Verdict state: **CANNOT EVALUATE** (a validity gate failed; nothing is concluded about the method).
- **Cause (read from the llmcompressor 0.15.0 wheel by the advisor):** `requant_quantize.py` imported `AWQModifier` from the DEPRECATED path `llmcompressor.modifiers.awq`. In 0.15.0 that name is a shim function returning `[AWQTransformModifier(**awq_kwargs), QuantizationModifier(**quant_kwargs)]`; called with no arguments it adds an EMPTY `QuantizationModifier` (`has_config()` False), and the recipe becomes nested.
- **The fix (cause only):** import `AWQModifier` from `llmcompressor.modifiers.transform.awq`. **Recipe unchanged** (`[AWQModifier(), QuantizationModifier(ignore=["lm_head"], scheme="W4A16_ASYM", targets=["Linear"])]`, sequential pipeline, CPU offload), **calibration unchanged** (the same 256 pinned ids), no threshold or bar changed. Nothing else was touched.
- **New pre-flight (cell 2, inside the llmc venv, CPU only, before the base download):** build the recipe exactly as `run()` does and assert it is a flat list of exactly 2 modifiers, the first the transform `AWQModifier`, the second a `QuantizationModifier` with `has_config()` True. A failure costs minutes, not GPU time. The same check runs at the start of `run()`.
- **This is the ONE allowed retry** for the quantize step (the kaggle plan's stop rule (b): fix the cause and retry ONCE with the SAME calibration). A second failure, or any bar missed, ends route (ii) as the plan states.
- **Checked on the PC against the REAL library** (uv venv, Python 3.12, `llmcompressor==0.15.0`, torch 2.14.1, CPU): `requant_quantize.py --preflight-recipe` prints `recipe ok: [AWQModifier, QuantizationModifier], QuantizationModifier.has_config() True` (exit 0). Negative control on the same install: the OLD deprecated import builds `[[AWQModifier, QuantizationModifier], QuantizationModifier]` (the nested recipe) and `verify_recipe` fails it ("the first modifier is a list, not the transform AWQModifier"), i.e. the requant1 shape is reproduced and caught offline. Tests: `tests/test_requant_notebook.py` (stand-ins for each shape, and the notebook runs the pre-flight before the base download).

## requant2 CANNOT EVALUATE; the full ckpt-1400 requant test is DROPPED; a 30-minute PIPELINE CHECK replaces it (founder, 2026-12-12)
- **requant2** was stopped by the founder after ~7.4 h, ~6.8 h of it inside `quantize` with no exit line (expected 1-3 h). Verdict state: **CANNOT EVALUATE**. Nothing is concluded about the method.
- **The requant diagnostic is NOT run and NO bars were tested.** The quota left (~22 h) does not allow it. v18 will use this pipeline at plan step 3.
- **Advisor's suspicion (UNCONFIRMED):** the llmc venv installs torch>=2.10 from PyPI whose CUDA build may need a newer driver than Kaggle's, so llmcompressor silently compresses on the CPU ("No accelerator available!").
- **What replaces it:** `qwen17_kaggle/requant_check_qwen17.ipynb` (HARD 30-minute budget, T4 x2): (1) torch with a CUDA the driver can run, `torch.cuda.is_available()`, T4, fp16 matmul in BOTH venvs; (2) a tiny end to end on Qwen3-0.6B (dummy LoRA merge, the exact recipe on CUDA, vLLM 0.33.0 load and one reply); (3) the real Qwen3-14B quantize timed on layers 1-2, projection printed, then killed. It evaluates nothing. Report uploaded in ONE commit (`python scripts/qwen17/fetch_run_report.py requant_check`).
- **Also fixed in `requant_qwen17.ipynb` (not run):** the torch build matched to the driver, a GPU pre-flight before any download, streamed per-layer progress, a monitor that kills the quantizer if no new layer appears for 25 minutes or the projection exceeds 3.5 h (a kill is CANNOT EVALUATE), and a quantizer that refuses to run without a visible GPU. Recipe, calibration and bars are untouched.

