# STAGE 2 FOR v21: NOT RUN

Two notebooks. The SMOKE can run now. **The real one does not exist yet: the generator refuses to write it until every input below is there.**

## A. SMOKE, any time
| | |
|---|---|
| Notebook | import `qwen17_kaggle/eval_vllm_awq_v21_SMOKE_qwen17.ipynb` |
| Accelerator | GPU T4 x2. Internet: On |
| Secrets | `AFRICA_GIANTS`, `OPENROUTER_API_KEY` |
| Dataset | none |
| Time | about 25 GPU minutes (an estimate: v20's smoke took 0.38 h). Judge: under $0.01 |
| Run | Save Version, then Save & Run All. No edits |

It uses the v20 adapter, open practice rows and the v20 classifier. It reads nothing sealed, uploads nothing, and its numbers never count. **Its decision will read CANNOT EVALUATE or NO-GO. That is expected**: most suites are left out. What matters is that all seven cells finish and cell 5 ends with `exit codes: {0: 0, 1: 0}`.

**Send me:** the `exit codes` line, every line that starts with `RELAY |`, and the block that starts `STAGE 2 v21:`. If a cell fails, send its last 20 lines.

**Not covered by the smoke:** the 400-question judge step, because only 20 gate rows run. The live re-judge runs the same code with the same keys before stage 2.

## B. The real run, ONCE
**Waits for, in this order:**
1. Your answers to the 41 gate keys, then the live re-judge (`kaggle/RUN_V21_LIVE_REJUDGE.md`).
2. The frozen v21 dataset, then the classifier (`kaggle/RUN_V21_W5_CLASSIFIER.md`).
3. Training finished (`kaggle/RUN_V21_TRAIN.md`), then the DEV check with PASS (`kaggle/RUN_V21_DEV_CHECK.md`).
4. The two sealed files frozen (`docs/sealed_v21_schema.md`).

I put each value into `scripts/qwen17/v21_stage2_pin.json`, push, and write the notebook with that commit. You then import `qwen17_kaggle/eval_vllm_awq_v21_qwen17.ipynb` with the same settings as above.

**Cost (R46).** About 7.5 GPU hours on Kaggle's free quota: an estimate, from v19's 6.46 h plus 130 more sealed questions and 40 more safety messages. The notebook stops itself at 10.5 h and keeps what it has. Judge: about $0.31. No Modal cost.

**Send me** the same lines as for the smoke, plus the `SEALED v21` block. Counts and ids only. Never paste a sealed question or reply.

**After it.** The decision can read PROVISIONAL. Then two things need a person: the N1 queue, and any PARTIAL reply the code could not settle. The decision is then computed again from the stored numbers, with no new run. If it crashes, there is no automatic rerun.
