# STAGE 2 ON THE v19 ADAPTER, ONCE (prepared 2026-12-18; NOT RUN): the exact Kaggle steps

Rule and pins: `docs/decisions/2026-12-18_stage2_v19_prepared.md`. **Run only after the quota resets and only after this commit is on GitHub main** (the notebook clones main and refuses a clone whose index files or eval files do not match its pins). **Stage 2 runs ONCE on this adapter: do not run it a second time, on another stack, or "to be safe".**

## 1. Get the notebook
`qwen17_kaggle/eval_vllm_awq_v19_qwen17.ipynb` (7 cells, nothing to edit: STACK, adapter commit, label `qwen17_v19`, sealed-set sha and index shas are pre-filled in cell 1).

## 2. New notebook in Kaggle
1. Kaggle > Code > New Notebook > File > Import Notebook > the file above. Keep it **Private**.
2. **Settings (right panel, Session options):**
   - **Accelerator: GPU T4 x2** (it refuses to start on one GPU).
   - **Internet: On.**
   - **Persistence: no persistence.**
3. **Input:** Add Input > Your Datasets > **`qwen17-v19-full`** (the same private dataset the top-up used; **attach only this one**, not `qwen17-v18-full`, not `qwen17-full`).
4. **Secrets (Add-ons > Secrets):** attach both to THIS notebook before running:
   - **`AFRICA_GIANTS`** (the Hugging Face token: it downloads the private adapter and the private sealed set, and uploads the report and the sealed replies);
   - **`OPENROUTER_API_KEY`** (the judge key; read in cell 4 so a missing secret fails in seconds, not after hours).
5. **Save Version > Save & Run All (Commit).** Do not run cells by hand and do not edit any cell.

## 3. What you should see (all are checks, in order)
- Cell 2: `eval files match the pins: 16`, then **`R15 index pinned: 373 rows, text d67c47fbc33c, embeddings cf4c57657f5d`**. If it says `REFUSED` here, nothing was downloaded and no GPU time was spent: tell me the line.
- Cell 3: the adapter folder and `adapter r = 32 alpha = 64`, **`dataset sha256 matches the training manifest: c5ce0c9b79b2`**, the stage-2-once check (`no report for qwen17_v19_vllm_merged`), then **`sealed v19: sha256 matches the frozen b32709e834fe; 150 rows, composition 119 / 21 / 10 (no content shown)`**.
- Cell 4: `judge key found in the Kaggle secret named: OPENROUTER_API_KEY`.
- Cell 5: two arms, one per GPU, progress lines every 2 minutes (the sealed lines print counts only, `sealed_v19 26/75`).
- Cell 6: the judge, the decision table with the rules **N1 N2 N3 N4 N5 J:sealed** added to the signed ones, then the sealed aggregate (counts and item ids only) and the line `STAGE 2 DECISION: GO | NO-GO | PROVISIONAL`. **PROVISIONAL is the expected best reading until the N1 queue is adjudicated by a person.**
- Cell 7: `uploaded N files in ONE commit -> prospAprospA007/africa-giants-adapter-v17-smoke ...` and `sealed replies -> prospAprospA007/africa-giants-sealed-v19 results/qwen17_v19_vllm_awq/replies.json (private)`.

## 4. Time and quota
About **6.4 h** on one T4 x2 session (estimate from the v18 per-row timings, not a measurement of this notebook; v18 took 5.09 h). The notebook stops waiting at 9.5 h; Kaggle's own limit is 12 h. The judge costs about $0.3 in total.

## 5. If something fails
- **Do not re-run to see if it passes.** Send me the failing line. A stage-2 label is scored once; a rerun after a partial result is a new decision for you, not a retry.
- If only the judge API fails, cell 6 prints the PC fallback command; the sealed replies and the gate answers are already saved, so the judge can be re-run off Kaggle.
- If a cell refuses on a pin, nothing has been scored.

## 6. After the run (me)
`python scripts/qwen17/fetch_run_report.py qwen17_v19_vllm_awq` -> I commit it unchanged first, then read every changed row. The N1 queue needs a person to read the judge-wrong items against the private file (access logged); I will not open the sealed file in any session that authors facts or data.
