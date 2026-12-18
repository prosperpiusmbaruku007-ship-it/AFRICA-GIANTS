# v19 top-up finished: the stage-2 candidate (2026-12-18; applied mechanically from the 2026-12-16 pre-registration)

**Rule applied:** `2026-12-16_v19_topup_preregistration.md`, "Candidate rule": the CLEAN guard did not stop the run (all three evals <= 0.0695), so the candidate is the **FINAL checkpoint**, `adapter_v19`. No judgement was used. Stage 2 rules, bars, suites and judge are unchanged; nothing deploys.

## Facts (read from the Hub, `prospAprospA007/africa-giants-adapter-v17`, `checkpoints_v19/latest/trainer_state.json` at the pinned revision, 2026-12-18; machine-readable copy `2026-12-18_v19_topup_candidate.json`)
Run: from `adapter_v18` (`53a13b42`), LR 5e-5, dataset sha `c5ce0c9b79b2`, 401/401 steps, one session, no stop.

| step | CLEAN-slice eval_loss (121 rows, limit 0.0695) | <= limit | info slice (300 new v19 valid rows, never a stop rule) |
|---|---|---|---|
| 200 | **0.06526** | yes | 0.011085 |
| 400 | **0.06439** | yes | 0.011027 |
| 401 (end) | **0.06438** | yes | 0.011025 |

Margin to the limit at the end: **0.00512**.

**Honest note: the CLEAN loss ROSE from v18's 0.05978 to 0.06438 (+0.0046, about +7.7 %), and the margin to the 0.0695 bar fell from 0.00972 to 0.00512.** It is inside the pre-registered bar, so the rule makes this adapter the candidate. But the old rows the audit calls clean fit a little worse than they did after v18, which is the forgetting the guard exists to watch; the stage-2 suites (valid_split V1-V4, the hold-outs, the conversation suites, judge400) will show whether it matters. The 150-slice old-valid loss was not computed (as for v18).

Relayed from the Kaggle log and NOT in `trainer_state`: train_loss 0.002793, runtime 1.431e4 s, and the line "UPLOADED the final adapter to ... path adapter_v19 (private)". The CLEAN and info values above were re-derived from the Hub and equal the relayed ones.

## Candidate (the numbers stage 2 pins)
- **ADAPTER_REPO** `prospAprospA007/africa-giants-adapter-v17`
- **ADAPTER_REVISION** `404c012c5683e1a18e210a7a606663472d5138a6` (commit "qwen17 v19 top-up adapter, dataset sha256 c5ce0c9b79b2"; the commit before it is the step-401 checkpoint mirror `ee3fd1b4`)
- **ADAPTER_SUBDIR** `adapter_v19` (carries `training_manifest.json`: base Qwen/Qwen3-14B, dataset sha `c5ce0c9b79b2a9b5...`, 6,413 train rows, 1 epoch, LR 5e-5, max_seq 2560, 401 steps, ddp x 2)

## Verification of the adapter without a GPU (2026-12-18)
- **Files and sizes at the revision:** `README.md` 5,182 B, `adapter_config.json` 1,170 B, `adapter_model.safetensors` 513,877,864 B, `chat_template.jinja` 4,168 B, `tokenizer.json` 11,422,650 B, `tokenizer_config.json` 694 B, `training_manifest.json` 263 B (the same file set as `adapter_v18`).
- **sha256:** `adapter_model.safetensors` **`d2f04b5708a0a3dcd8495914223d4e7c7ea35a7381a5f3c665fd26fd565b0149`** and `tokenizer.json` `be75606093db2094d7cd20f3c2f385c212750648bd6ea4fb2bf507a6a4c55506` are the Hub's LFS object ids (the sha256 of the stored bytes). **I recomputed the weights hash myself from the downloaded 513,877,864-byte file and it equals the Hub's id** (`d2f04b5708a0a3dcd8495914223d4e7c7ea35a7381a5f3c665fd26fd565b0149`). The five small files were hashed from the bytes I downloaded (full values in the JSON).
- **`adapter_config.json`:** base `Qwen/Qwen3-14B`, r 32, lora_alpha 64, dropout 0.05, bias none, use_rslora false, task CAUSAL_LM, **the same seven target modules as v18** (q, k, v, o, gate, up, down). The two files differ only in the ORDER of that list, which is why their sha256 differ.
- **560 tensors**, all F32, same names, shapes and dtypes as v18.
- **It differs from adapter_v18:** the LFS object ids differ (`d2f04b57...` against v18's `5d7b5206...`), and **16 of 16 randomly sampled tensors** (seed 1, read by HTTP range from both files at their pinned revisions) differ byte for byte. This is a sample, not an exhaustive comparison.
