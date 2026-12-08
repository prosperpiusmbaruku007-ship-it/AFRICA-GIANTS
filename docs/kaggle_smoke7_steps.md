# Smoke #7 (2026-12-08): memory-lean resume + the Hugging Face path. Plain-Python cells only.

**Smoke #6:** phase A PASSED (12 steps including the 20 longest rows, max 1,078 tokens, about 37 s/step, loss 0.428 to 0.296, eval 0.453). Phase B (fresh-process resume from checkpoint-12) FAILED with CUDA OOM on the FIRST forward after
resume (14.40 GB in use, 13.94 GB allocated, GPU 0). **Cause (read in the transformers and bitsandbytes sources, not guessed):** with 2 processes transformers loads `optimizer.pt` straight onto each GPU, and bitsandbytes' `load_state_dict`
then deep-copies it and moves `state1/state2` to the GPU as ORDINARY tensors, whereas a fresh paged optimizer keeps them in paged (unified) memory that the GPU can evict and torch's allocator does not count. That is roughly 1 GB more
than phase A, on a T4 already at about 13 GB.

## What changed (all tested on CPU; none of it has run on a GPU yet)
1. **Memory-lean resume.** The worker reads `optimizer.pt` on the CPU, loads it with `move_to_device=False` (so nothing goes to the GPU), then `place_optimizer_state` puts `state1/state2` of every parameter with at least 100,000 elements back
   into PAGED memory and the small tensors on the device; `gc.collect()` + `empty_cache()` follow and the log prints the GPU memory after the load. (Loading on the CPU alone would not have been enough: bitsandbytes moves the state to the GPU unless told not to.)
2. **Fallback flag `RESUME_OPTIMIZER`** (cell 1, default True). False = weights + global step + LR schedule are restored and the optimizer starts FRESH (Adam moments re-warm over a few steps); logged as `RESUME_OPTIMIZER=False`.
3. **The phase-A report is written and printed BEFORE phase B starts** (`PHASE A REPORT`, also `smoke_phase_a_report.json`): peak allocated and reserved per GPU, step time, loss, the longest row trained, the checkpoint step, the mirror time.
   **If the phase-A peak is above 13.0 GB on either GPU it prints a HEADROOM PROPOSAL (not applied):** LORA_R 64 to 32 with LORA_ALPHA 128 to 64 (alpha/r stays 2): about 1 GB less allocated per GPU (257 M to 128 M trainable parameters), at some cost in adapter capacity. The rank is never changed without your word.
4. **`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`** is set in the environment of the `torch.distributed.run` children (and again inside the worker before torch is imported); the worker log prints the value.
5. **The Hugging Face path is tested, to the SMOKE repo only.** After phase A rank 0 mirrors checkpoint-12 to `prospAprospA007/africa-giants-adapter-v17-smoke` (`checkpoints/latest`). Then the notebook DELETES the local checkpoint and `/kaggle/working/hf_resume`,
   downloads the checkpoint from the -smoke repo and phase B (fresh processes) resumes from that DOWNLOADED copy, exactly as session 2 of the full run will. Smoke mode can write only to the -smoke repo, full mode only to the v17 repo, and no third repo is accepted
   (`upload_guard`, pinned by tests that also run a refused-repo case for each mode).
6. **The token** is read from the Kaggle secret `HF_TOKEN`, then `AFRICA_GIANTS`; the log says which NAME was found, never the value; it reaches the worker only through its process environment (never a file, never the config).

## Before you run it
- Both private repos exist: `prospAprospA007/africa-giants-adapter-v17-smoke` and `prospAprospA007/africa-giants-adapter-v17`.
- The Kaggle secret (`AFRICA_GIANTS` or `HF_TOKEN`: fine-grained, write on those two repos only) is attached to the notebook (Add-ons > Secrets, toggle on).

## Steps
1. Kaggle > Datasets > New Dataset: upload the 3 files from `C:\Users\jhjh\AFRICA-GIANTS\scratch\kaggle_bundle_smoke7\` (same 192 rows as smoke #6: the 20 longest + random). Title `qwen17-smoke7`. Private.
2. New Notebook > File > Import Notebook > `qwen17_kaggle/train_qwen17.ipynb` from the repo (the commit that carries this document). Do NOT reuse the smoke #6 notebook.
3. Settings: Accelerator **GPU T4 x2**; Internet **On**; Persistence **No persistence**; Input: `qwen17-smoke7` only; the secret attached.
4. Cell 1 stays `MODE = "smoke"`, `PARALLEL = "ddp"`, `RESUME_OPTIMIZER = True`. Run > Run All (about 30 minutes: two model loads per GPU plus the upload and the download).

## What to read
- Cell 5 start: `Hugging Face token found in the Kaggle secret named: <NAME>`.
- Worker start: `worker env: PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True | hf token present: True | upload target for this mode: ...-smoke`.
- **`PHASE A REPORT`** (printed before phase B): `peak_allocated_gb_per_gpu`, `peak_reserved_gb_per_gpu`, `sec_per_optimizer_step` (about 37), loss, `mirrored_to` the -smoke repo, `mirror_seconds`. A HEADROOM line, if present, is the r=32 proposal.
- Phase B: `RESUME from hub /kaggle/working/hf_resume/checkpoints/latest at step 12`, `RESUME: optimizer state loaded on the CPU and re-placed (paged: True)`, `RESUME: GPU memory allocated after loading the checkpoint: X GB`, then 2 more steps.
- `SMOKE REPORT`: `resume_ok True`, `resumed_from_step 12`, `resumed_from hub (...-smoke)`, `resume_peak_gb_max` and `resume_peak_reserved_gb_max` (the numbers that decide whether session 2 can start), `alloc_after_resume_load_gb`.

## If phase B still runs out of memory
Send the log and the PHASE A REPORT. Then, in this order, and only with your word: (1) set `RESUME_OPTIMIZER = False` in cell 1 and run again (the fallback; the cost is a few steps of Adam re-warm-up on each session 2); (2) the r=32 proposal above if the phase-A peak is above 13.0 GB. Do not change anything else.
