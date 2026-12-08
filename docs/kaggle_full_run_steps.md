# FULL RUN steps (qwen17): QLoRA (rank 32) on Qwen3-14B, DDP on 2 x T4, 2 epochs, two sessions plus a short third. Updated 2026-12-08 after smoke #7 PASSED.

**What it trains:** `datasets/qwen17` as built 2026-12-08 (train 13,454 / valid 1,520 rows, dataset sha256 `5c5df31c002a41cbc70d5af914a82c1450991ccdefaafb771594c7919d51cc0a`, average 507.6 tokens per row, 6.83 M tokens per epoch).
**Gate:** R50 is CLEARED for exactly this hash (`python scripts/qwen17/training_gate.py` exits 0: audit 0 failures over all rows; the founder approved the 30-row sample, seed 1549660956). A rebuild voids it. The bundle's receipt says `CLEARED`; the notebook refuses a smoke bundle in full mode and a bundle whose bytes do not match its receipt.
**LoRA rank (founder, 2026-12-08): r = 32, alpha = 64** (alpha/r stays 2; it was 64 / 128). Smoke #7 at r = 64 peaked at 13.54 GB allocated / 14.16 GB reserved per T4 (15 GB cards): too little headroom for a 22 h run. Halving the rank halves the LoRA parameters
(about 257 M to about 128 M: the log line `trainable params:` should show about 128 M), which frees about 1 GB per GPU: **expected peak about 12.6 GB allocated** (an estimate from the parameter count, not a measurement; there is no further smoke).
**Speed (smoke #7): 46.7 s per optimizer step** (smoke #5 was 37.5 s on a lighter 10 steps; this one includes the longest rows). 841 steps per epoch, 1,682 steps in all = **about 21.8 h of training plus evaluation and checkpoint uploads: about 22 h**.
**Sessions:** Kaggle stops a session at 12 h and the notebook stops cleanly at 11.0 h after about 15 minutes of loading, so one session does about 820 steps. **Session 1 ends around step 800-830, session 2 around step 1,620-1,660, and a SHORT third session
(about 20-60 steps, under an hour) finishes the run and uploads the adapter.** In all about 23 h of the 30 h weekly quota (about 7 h of margin: a session lost to a crash costs at most the steps since the last 100-step checkpoint, about 78 minutes).
**Output:** the final LoRA adapter, uploaded to the PRIVATE repo `prospAprospA007/africa-giants-adapter-v17`. Full mode writes to that repo only; smoke mode (not used here) writes only to `...-v17-smoke`; both asserted in code.

## Before the first session (once)
1. **The Hugging Face repos.** Both private repos exist: `prospAprospA007/africa-giants-adapter-v17` (the run) and `...-v17-smoke`. The smoke tests already wrote to the -smoke repo only. If the v17 repo ever holds files from a test, empty its `checkpoints/` folder before session 1.
2. **The token / secret.** The notebook reads the Kaggle secret named `HF_TOKEN`, then `AFRICA_GIANTS` (your existing secret works). It must have Write on `prospAprospA007/africa-giants-adapter-v17`. The log prints which NAME it found, never the value. **Never paste the token into chat, a file or a notebook cell.**
3. **The dataset.** Kaggle > Datasets > New Dataset. Upload the 3 files from `C:\Users\jhjh\AFRICA-GIANTS\scratch\kaggle_bundle_full\` (`train.jsonl` 32 MB, `valid.jsonl` 4 MB, `training_receipt.json`). Title it **`qwen17-full`** (the path must contain "qwen17"). Visibility **Private** (training data: never public).
4. **The notebook.** Kaggle > Code > New Notebook > File > Import Notebook > upload `qwen17_kaggle/train_qwen17.ipynb` from the repo (the one from the commit that carries this document: cell 1 reads `LORA_R, LORA_ALPHA, LORA_DROPOUT = 32, 64, 0.05`; 7 cells; cell 4 holds the embedded worker, pinned by sha256).
5. **Settings** (right panel): Session options > Accelerator **GPU T4 x2**; Internet **On**; Persistence **No persistence** (the checkpoints live in the Hugging Face repo); Add Input: `qwen17-full` ONLY (no smoke dataset); Add-ons > Secrets: your secret attached (toggle ON).
6. **Cell 1:** change `MODE = "smoke"` to `MODE = "full"`. Leave `EPOCHS = 2`, `PARALLEL = "ddp"`, `RESUME_OPTIMIZER = True`, `SAVE_EVERY = 100`, `SESSION_LIMIT_HOURS = 11.0`, `LORA_R/LORA_ALPHA = 32/64` as they are. Change nothing else. Then **Save Version** so this exact notebook (MODE full) is what every later session re-runs.

## Session 1
Run it as **Save Version > Save & Run All (Commit)** (a committed run keeps going if you close the browser). Check the log at these points:
- **Start (first 15 minutes):** `GPU Tesla T4 x 2`, `compute capability [7, 7]`, `bf16: False`, `PARALLEL ddp`, `processes 2`; `Hugging Face token found in the Kaggle secret named: <NAME>`; `bundle OK: sha256 5c5df31c002a | train 13454 | valid 1520 | gate CLEARED`;
  `LAUNCH: ... torch.distributed.run ... --nproc_per_node=2`; `worker env: PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True | hf token present: True | upload target for this mode: .../africa-giants-adapter-v17` (it must say v17 and NOT -smoke);
  `train encoded 13454 of 13454 | dropped too long 0 | dropped tokenisation boundary 0`; `tokens per row: ... avg 508`; **`trainable params: ... ~128 M`** (about 128 million; about 257 million would mean the rank is still 64: stop and tell me); **no** line starting `RESUME from` (nothing exists yet).
  A different sha256, a count other than 13454 / 1520, `gate` not CLEARED, an upload target ending `-smoke`, or any dropped row: STOP the run and tell me.
- **Training:** loss lines every 5 steps; it starts around 0.4 (smoke #7: 0.43) and should fall to about 0.15-0.2 within a few hundred steps. `eval_loss` every 200 steps (smoke: about 0.45 at step 12): it should fall and then flatten; if it RISES for two evaluations in a row, tell me. **NaN or inf loss: stop and tell me.**
  A step takes about 47 s: step 100 is about 78 minutes in.
- **Every 100 steps:** `mirrored checkpoint-N to prospAprospA007/africa-giants-adapter-v17`. This is what makes a stop harmless. `MIRROR FAILED` lines are warnings (training continues) but mean the next checkpoint is the only safety: tell me if it repeats.
- **End of the session (about 11 h, around step 800-830):** `SESSION LIMIT reached at step N : saving and stopping`, then `mirrored checkpoint-N`, then `NOT FINISHED: run the notebook again (it resumes)`. That is the EXPECTED end of session 1. Write down N.

## How to start each NEXT session (2, and 3 if needed), after the previous one has stopped
1. **Confirm the previous session is over:** the Kaggle notebook's run shows **Complete** (not Running) and its log ends with `NOT FINISHED: run the notebook again (it resumes)`. Never run two sessions at once.
2. **Confirm the checkpoint is on the hub:** huggingface.co > `prospAprospA007/africa-giants-adapter-v17` > Files: `checkpoints/latest/trainer_state.json` exists and its last commit is `checkpoint checkpoint-N` with N equal to the step the log said (or the last multiple of 100 if the session crashed). If it is missing, do not start: tell me.
3. **Start it:** open the SAME notebook (the one saved with `MODE = "full"`), **Save Version > Save & Run All (Commit)**. Do not re-import the file and do not touch cell 1. Settings stay as in session 1: **T4 x2** (the resume needs the same 2 processes), input `qwen17-full` only, the secret attached. You do NOT need to attach the previous session's output: the notebook finds the newest checkpoint in the Hugging Face repo.
4. **Check the first 15 minutes of the log:**
   - the same start checks as session 1 (sha256, 13454 / 1520, 0 dropped, upload target v17, `trainable params ~128 M`);
   - `RESUME from hub /kaggle/working/hf_resume/checkpoints/latest at step N` with N matching step 2, then `RESUME: optimizer state loaded on the CPU and re-placed (paged: True)` and `RESUME: GPU memory allocated after loading the checkpoint: X GB` (smoke #7 at r=64: 11.18 GB; expect roughly 10.5-11 GB at r=32, an estimate).
     **If there is no RESUME line, STOP immediately** (it would start from zero and overwrite the mirror) and tell me;
   - the loss continues from where it was (not back at 0.4) and `eval_loss` appears at the next multiple of 200.
5. **Where each session should end:** session 2 stops at the 11 h limit around step 1,620-1,660 with `NOT FINISHED` (expected): start session 3 exactly as above. **Session 3 runs the last 20-60 steps and ends with `rank 0 global_step 1682 of 1682 | finished: True`, then `UPLOADED the final adapter to prospAprospA007/africa-giants-adapter-v17 (private)`.**
   That line is the finish: the repo then holds the adapter and `training_manifest.json` (dataset sha256, 2 epochs, 1,682 steps, DDP, 2 processes). (If speed turns out faster and session 2 finishes the run, you will see that line already in session 2 and there is no session 3.)
6. After every session tell me: the step it stopped at, the last train loss, the last `eval_loss`, the wall time, and the peak memory lines if the log shows any.

## If a session stops early
- **Kaggle kills it (12 h, a crash, a lost connection):** at most the steps since the last `mirrored checkpoint-N` are lost (up to about 78 minutes). Start the next session exactly as above; it resumes from the newest mirrored checkpoint. This can be repeated; it costs only the lost steps.
- **`NOT FINISHED` after session 3:** it hit the limit again (slower than 47 s/step, or lost sessions). Start another the same way; the weekly quota is the only limit.
- **The weekly quota ends mid-run:** wait for the reset (Settings > Accelerator quota); the checkpoint is safe in the repo; then continue.
- **Out of memory, a CUDA error, or `the training worker exited with code N`:** the notebook prints the last 40 log lines; send them to me. Do NOT change MAX_SEQ, the batch size, the rank or PARALLEL on your own (the longest row is 1,078 tokens, none exceeds MAX_SEQ 2,560). If the resume (not training) runs out of memory, the documented fallback is `RESUME_OPTIMIZER = False` in cell 1, only with my word.
- **403 / permission errors on upload:** the token cannot write to the v17 repo: check the secret (Write on that repo, attached to this notebook). Training continues without mirroring, so fix it before the next 100 steps; the local checkpoint exists in that session only.
- **Something looks wrong with the data or the loss:** stop the session, do not delete the repo, and tell me; the mirrored checkpoints are kept.

## After it finishes
Nothing is deployed by this run. The adapter goes live only together with the short prompts in one window (`docs/deploy_plan_post_training.md`, "Hard dependency"), after the eval gates. The first post-training data update (queued, NOT applied now) is in `docs/post_training_queue.md`.
