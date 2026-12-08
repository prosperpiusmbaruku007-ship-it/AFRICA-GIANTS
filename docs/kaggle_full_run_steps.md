# FULL RUN steps (qwen17): QLoRA on Qwen3-14B, DDP on 2 x T4, 2 epochs, two sessions. Written 2026-12-08; run it only after smoke #7 PASSES (it tests the resume from the Hugging Face repo, the thing session 2 depends on; smoke #6 passed phase A and ran out of memory in the resume).

**What it trains:** `datasets/qwen17` as built 2026-12-08 (train 13,454 / valid 1,520 rows, dataset sha256 `5c5df31c002a41cbc70d5af914a82c1450991ccdefaafb771594c7919d51cc0a`, average 507.6 tokens per row, 6.83 M tokens per epoch).
**Gate:** R50 is CLEARED for exactly this hash (`python scripts/qwen17/training_gate.py` exits 0: audit 0 failures over all rows; the founder approved the 30-row sample, seed 1549660956, 2026-12-08). A rebuild voids it. The bundle's receipt says `CLEARED`; the notebook refuses a smoke bundle in full mode and a bundle whose bytes do not match its receipt.
**Expected cost** (from smoke #5, 37.5 s per optimizer step; smoke #6 will refine it): 841 steps per epoch, 1,682 steps in all = about 17.5 h of GPU plus evaluation and checkpoint uploads, i.e. **two sessions** (Kaggle stops a session at 12 h; the notebook stops cleanly at 11 h) and about 18-19 h of the 30 h weekly quota.
**Output:** the final LoRA adapter, uploaded to the PRIVATE repo `prospAprospA007/africa-giants-adapter-v17`. The notebook may write to that one repo only (asserted in the code before every upload).

## Before the first session (once)
1. **The Hugging Face repos.** Both private repos exist (you created them): `prospAprospA007/africa-giants-adapter-v17` (the run) and `...-v17-smoke` (smoke tests). If the v17 repo ever holds files from a smoke test, empty its `checkpoints/` folder before session 1.
2. **The token.** huggingface.co > Settings > Access Tokens > Create new token > **Fine-grained**. Under "Repositories permissions" add ONLY `prospAprospA007/africa-giants-adapter-v17` with **Write**; no other repo, no org permissions, no "create repos". Name it `qwen17-kaggle`. Copy it once.
   **Never paste the token into this chat, a file in the repo, or a notebook cell.** It goes only into the Kaggle secret below.
3. **The dataset.** Kaggle > Datasets > New Dataset. Upload the 3 files from `C:\Users\jhjh\AFRICA-GIANTS\scratch\kaggle_bundle_full\` (`train.jsonl` 32 MB, `valid.jsonl` 4 MB, `training_receipt.json`). Title it **`qwen17-full`** (the path must contain "qwen17"). Visibility **Private** (it is training data: never public).
4. **The notebook.** Kaggle > Code > New Notebook > File > Import Notebook > upload `qwen17_kaggle/train_qwen17.ipynb` from the repo (the one from the commit that carries this document; 7 cells; cell 4 holds the embedded worker, pinned by sha256).
5. **Settings** (right panel): Session options > Accelerator **GPU T4 x2**; Internet **On**; Persistence **No persistence** (the checkpoints live in the Hugging Face repo, not on Kaggle). Add Input: `qwen17-full` ONLY (no smoke dataset).
6. **The secret.** Add-ons > Secrets: the notebook reads the secret named **`HF_TOKEN`**, then **`AFRICA_GIANTS`** (your existing secret works); the log prints which NAME it found, never the value. Make sure the toggle "attached to this notebook" is ON. The token must have Write on `prospAprospA007/africa-giants-adapter-v17` (full mode writes ONLY there; smoke mode writes ONLY to `...-v17-smoke`).
7. **Cell 1:** change `MODE = "smoke"` to `MODE = "full"`. Leave `EPOCHS = 2`, `PARALLEL = "ddp"`, `SAVE_EVERY = 100`, `SESSION_LIMIT_HOURS = 11.0` as they are. Change nothing else.

## Session 1
Run it as **Save Version > Save & Run All (Commit)** with the same settings (a committed run keeps going if you close the browser; an interactive session can be dropped for inactivity). Check the log at these points:
- **Start (first 10 minutes):** `GPU Tesla T4 x 2`, `compute capability [7, 7]`, `bf16: False`, `PARALLEL ddp`, `processes 2`; `bundle OK: sha256 5c5df31c002a | train 13454 | valid 1520 | gate CLEARED`;
  `LAUNCH: ... torch.distributed.run ... --nproc_per_node=2`; `train encoded 13454 of 13454 | dropped too long 0 | dropped tokenisation boundary 0`; `tokens per row: ... avg 508`; `trainable params: ...`; **no** line starting `RESUME from` (nothing exists yet).
  A different sha256, a count other than 13454 / 1520, `gate` not CLEARED, or any dropped row: STOP the run and tell me.
- **Training:** loss lines every 5 steps; it starts around 0.4 and should fall to about 0.15-0.2 within the first few hundred steps (smoke #5: 0.391 to 0.179 in 10 steps). `eval_loss` every 200 steps (smoke #5 first eval 0.437): it should fall and then flatten; if it RISES for two evaluations in a row, tell me. **NaN or inf loss: stop and tell me.**
  A step takes about 37.5 s: step 100 is about one hour in.
- **Every 100 steps:** `mirrored checkpoint-N to prospAprospA007/africa-giants-adapter-v17`. This is what makes a stop harmless. `MIRROR FAILED` lines are warnings (training continues) but mean the next checkpoint is your only safety: tell me if it repeats.
- **End of the session (about 11 h, around step 1,000):** `SESSION LIMIT reached at step N : saving and stopping`, then `mirrored checkpoint-N`, then `NOT FINISHED: run the notebook again (it resumes)`. That is the EXPECTED end of session 1. Write down N.

## Session 2 (resumes from the mirrored checkpoint)
1. Wait until session 1 has fully finished (the last mirror must be uploaded). Never run two sessions at once.
2. Open the same notebook (or re-import the same file), settings exactly as above (**T4 x2 again**: the resume needs the same 2 processes; **same dataset `qwen17-full`**), `MODE = "full"`, secret attached. Save & Run All again. You do NOT need to attach session 1's output: the notebook finds the newest checkpoint in the Hugging Face repo.
3. Check the log:
   - `RESUME from hub /kaggle/working/hf_resume/checkpoints/latest at step N` with N equal to the step session 1 stopped at (or its last mirrored multiple of 100), then `RESUME: optimizer state loaded on the CPU and re-placed (paged: True)` and `RESUME: GPU memory allocated after loading the checkpoint: X GB`. **If there is no RESUME line, STOP immediately** (it would start from zero and overwrite the mirror) and tell me. If `RESUME_OPTIMIZER = False` was set (the fallback, only with my word) the log says `RESUME_OPTIMIZER=False ... starts FRESH`.
   - the same start checks as session 1 (sha256, 13454 / 1520, 0 dropped rows); the loss continues from where it was (not back at 0.4); `eval_loss` at the next multiple of 200.
   - the end: `rank 0 global_step 1682 of 1682 | finished: True`, then **`UPLOADED the final adapter to prospAprospA007/africa-giants-adapter-v17 (private)`**. That line is the finish. The repo then holds the adapter and `training_manifest.json` (dataset sha256, 2 epochs, 1,682 steps).
4. Tell me the final train loss, the last `eval_loss`, and the wall time of each session.

## If a session stops early
- **Kaggle kills it (12 h, a crash, a lost connection):** at most the steps since the last `mirrored checkpoint-N` are lost (up to about 1 hour). Just run the notebook again, exactly as for session 2: it resumes from the newest mirrored checkpoint. This can be repeated; it costs only the lost steps.
- **`NOT FINISHED` after session 2:** it hit the 11 h limit before step 1,682 (slower than 37.5 s/step, or restarts). Run it a third time the same way.
- **The weekly quota ends mid-run:** wait for the reset (Settings > Accelerator quota); the checkpoint is safe in the repo; then run again.
- **Out of memory, a CUDA error, or `the training worker exited with code N`:** the notebook prints the last 40 log lines; send them to me. Do NOT change MAX_SEQ, the batch size or PARALLEL on your own (the longest row in the dataset is 1,078 tokens, none exceeds MAX_SEQ 2,560). If DDP itself fails, the fallback is `PARALLEL = "split"` (about 6x slower: ask me first, because the hours then exceed the quota).
- **403 / permission errors on upload:** the token cannot write to the v17 repo: check step 2 (Write on that repo, the secret named exactly `HF_TOKEN`, attached to this notebook). Training continues without mirroring, so fix it before the next 100 steps; the local checkpoint exists in that session only.
- **Something looks wrong with the data or the loss:** stop the session, do not delete the repo, and tell me; the mirrored checkpoints are kept.

## After it finishes
Nothing is deployed by this run. The adapter goes live only together with the short prompts in one window (`docs/deploy_plan_post_training.md`, "Hard dependency"), after the eval gates. The first post-training data update (queued, NOT applied now) is in `docs/post_training_queue.md`.
