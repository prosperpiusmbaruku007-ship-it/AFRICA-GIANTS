# STAGE 2 FOR v21: STOPPED. The DEV check does not predict GO (2026-12-31), so the real run is not spent

Two notebooks. The SMOKE passed on 2026-12-30; it does not need to run again. **The real one does not exist yet: the generator refuses to write it until every input below is there.**

## A. SMOKE: PASSED (commit `9c984e32`)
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

**Added after the smoke (2026-12-30):** cell 3 now installs the scikit-learn and joblib versions the classifier was trained with, before it downloads anything else. It prints `RELAY | classifier environment: ...`. If the install fails, the notebook stops there: no sealed file is read and stage 2 is not spent. The DEV-check smoke runs the same install.

**Not covered by the smoke:** the 400-question judge step, because only 20 gate rows run. The live re-judge runs the same code with the same keys before stage 2.

## B. The real run, ONCE
**Waits for, in this order:**
1. ~~The 41 gate keys and the live re-judge~~ DONE: the judge400 bar is 0.8378.
2. ~~The frozen v21 dataset~~ DONE (2026-12-30). ~~The classifier~~ DONE (2026-12-30): tau, artifact hash and commit are pinned.
3. ~~Training~~ DONE (2026-12-31), the final adapter is known. **The DEV check with PASS: FAILED on 2026-12-31**, so stage 2 stops here (`docs/decisions/2026-12-31_v21_dev_check_result.md`).
4. ~~The two sealed files frozen~~ DONE (2026-12-30): both hashes and the Hugging Face commit are pinned. The notebook reads that commit only.

I put each value into `scripts/qwen17/v21_stage2_pin.json`, push, and write the notebook with that commit. You then import `qwen17_kaggle/eval_vllm_awq_v21_qwen17.ipynb` with the same settings as above.

**Cost (R46).** About 7.5 GPU hours on Kaggle's free quota: an estimate, from v19's 6.46 h plus 130 more sealed questions and 40 more safety messages. The notebook stops itself at 10.5 h and keeps what it has. Judge: about $0.31. No Modal cost.

**Send me** the same lines as for the smoke, plus the `SEALED v21` block. Counts and ids only. Never paste a sealed question or reply.

**If `J:sealed` is not ok: send me the line. Do not run stage 2 again.** The replies are already stored, so nothing needs the GPU. If the judge API failed, I send you `kaggle/RUN_V21_SEALED_REJUDGE.md` to run: one CPU cell that grades the stored replies again. It refuses if the sealed judge had answered. A failed gate judge (`Q:judge400`) is repaired the same way from the stored replies; I do that part.

### If the upload scan says files were withheld
A withheld file holds words that also stand in a sealed answer. This can be a coincidence. The scan is kept as strict as it is (your decision, 2026-12-30), so expect it on some files.

1. **Send me** the lines from `upload scan:` to the end of the list. They give file names and counts, no text.
2. **Look at the next line** to see where the files are:
   - `withheld files -> ...` means they are in the private repo `prospAprospA007/africa-giants-sealed-v21`, folder `results/qwen17_v21_vllm_awq/withheld/`. You have nothing to do.
   - `UPLOAD FAILED (private withheld files)` means they are only in this notebook's Output, folder `WITHHELD_PRIVATE/`. Open the notebook version, then Output, and download that folder to your PC. Then, on huggingface.co, open the private repo above and upload the files into `results/qwen17_v21_vllm_awq/withheld/`. Tell me when it is done.
3. **Keep them private.** Keep the Kaggle notebook private too. Never commit these files, never put them in the `-smoke` repo or in `chike-sources`, and never paste their text to me or in a chat.

A withheld file changes no score. The decision was made before the scan.

**After it.** The decision can read PROVISIONAL. Then two things need a person: the N1 queue, and any PARTIAL reply the code could not settle. The decision is then computed again from the stored numbers, with no new run. If it crashes, there is no automatic rerun.
